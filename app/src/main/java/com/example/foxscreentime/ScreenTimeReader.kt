package com.example.foxscreentime

import android.app.AppOpsManager
import android.app.usage.UsageEvents
import android.app.usage.UsageStatsManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Process
import java.util.Calendar

object ScreenTimeReader {

    // Коды событий UsageEvents (числа одинаковые на всех версиях Android)
    private const val EVENT_SCREEN_NON_INTERACTIVE = 16 // экран погас
    private const val EVENT_KEYGUARD_SHOWN = 17         // экран заблокирован

    @Suppress("DEPRECATION")
    fun hasUsageAccess(context: Context): Boolean {
        val appOpsManager =
            context.getSystemService(Context.APP_OPS_SERVICE) as AppOpsManager

        val mode = appOpsManager.checkOpNoThrow(
            AppOpsManager.OPSTR_GET_USAGE_STATS,
            Process.myUid(),
            context.packageName
        )

        return if (mode == AppOpsManager.MODE_DEFAULT) {
            context.checkCallingOrSelfPermission(
                android.Manifest.permission.PACKAGE_USAGE_STATS
            ) == PackageManager.PERMISSION_GRANTED
        } else {
            mode == AppOpsManager.MODE_ALLOWED
        }
    }

    /**
     * Экранное время с 00:00 до текущего момента.
     * Считаем по событиям "приложение вышло на передний план / ушло с него",
     * а лаунчер (рабочий стол) не учитываем, как и Digital Wellbeing.
     */
    @Suppress("DEPRECATION")
    fun getTodayScreenTimeMillis(context: Context): Long {
        if (!hasUsageAccess(context)) {
            return 0L
        }

        val nowMillis = System.currentTimeMillis()
        val startOfDayMillis = startOfToday()

        val usageStatsManager =
            context.getSystemService(Context.USAGE_STATS_SERVICE) as UsageStatsManager
        val events = usageStatsManager.queryEvents(startOfDayMillis, nowMillis)
            ?: return 0L

        val ignoredPackages = launcherPackages(context)
        val openSince = HashMap<String, Long>()
        val event = UsageEvents.Event()
        var total = 0L

        fun closeAll(at: Long) {
            for (since in openSince.values) {
                if (at > since) total += at - since
            }
            openSince.clear()
        }

        while (events.hasNextEvent()) {
            events.getNextEvent(event)

            when (event.eventType) {
                EVENT_SCREEN_NON_INTERACTIVE, EVENT_KEYGUARD_SHOWN -> {
                    closeAll(event.timeStamp)
                }

                UsageEvents.Event.MOVE_TO_FOREGROUND -> {
                    val pkg = event.packageName
                    if (pkg != null && pkg !in ignoredPackages && !openSince.containsKey(pkg)) {
                        openSince[pkg] = event.timeStamp
                    }
                }

                UsageEvents.Event.MOVE_TO_BACKGROUND -> {
                    val pkg = event.packageName
                    val since = if (pkg != null) openSince.remove(pkg) else null
                    if (since != null && event.timeStamp > since) {
                        total += event.timeStamp - since
                    }
                }
            }
        }

        // Приложение, которое открыто прямо сейчас
        closeAll(nowMillis)

        return total.coerceAtLeast(0L)
    }

    fun formatDuration(durationMillis: Long): String {
        val totalMinutes = durationMillis / 60_000L
        val hours = totalMinutes / 60L
        val minutes = totalMinutes % 60L

        return if (hours > 0) {
            "$hours ч $minutes мин"
        } else {
            "$minutes мин"
        }
    }

    private fun startOfToday(): Long {
        return Calendar.getInstance().apply {
            set(Calendar.HOUR_OF_DAY, 0)
            set(Calendar.MINUTE, 0)
            set(Calendar.SECOND, 0)
            set(Calendar.MILLISECOND, 0)
        }.timeInMillis
    }

    @Suppress("DEPRECATION")
    private fun launcherPackages(context: Context): Set<String> {
        val intent = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME)
        return context.packageManager
            .queryIntentActivities(intent, 0)
            .map { it.activityInfo.packageName }
            .toSet()
    }
}
