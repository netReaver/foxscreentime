package com.example.foxscreentime

import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Intent
import android.provider.Settings
import android.os.Bundle
import android.view.Gravity
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.glance.appwidget.updateAll
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        showScreen()
    }

    override fun onResume() {
        super.onResume()
        refreshWidgetAndScreen()
        offerWidgetOnce()
    }

    private fun refreshWidgetAndScreen() {
        lifecycleScope.launch {
            FoxWidget().updateAll(this@MainActivity)
            showScreen()
        }
    }

    private fun widgetComponent() = ComponentName(this, FoxWidgetReceiver::class.java)

    private fun hasWidgetOnScreen(): Boolean =
        AppWidgetManager.getInstance(this).getAppWidgetIds(widgetComponent()).isNotEmpty()

    /** Системное окно "Добавить виджет на главный экран?". Возвращает false, если лаунчер так не умеет. */
    private fun requestPinWidget(): Boolean {
        val manager = AppWidgetManager.getInstance(this)
        if (!manager.isRequestPinAppWidgetSupported) return false
        return manager.requestPinAppWidget(widgetComponent(), null, null)
    }

    /** Один раз при первом запуске, если виджета на экране ещё нет. */
    private fun offerWidgetOnce() {
        val prefs = getSharedPreferences("fox", MODE_PRIVATE)
        if (prefs.getBoolean("widget_offered", false) || hasWidgetOnScreen()) return
        if (requestPinWidget()) {
            prefs.edit().putBoolean("widget_offered", true).apply()
        }
    }

    private fun dp(value: Int): Int =
        (value * resources.displayMetrics.density).toInt()

    private fun showScreen() {
        val hasAccess = ScreenTimeReader.hasUsageAccess(this)
        val screenTime = ScreenTimeReader.getTodayScreenTimeMillis(this)
        val mood = FoxMoods.forScreenTime(screenTime)

        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(dp(24), dp(24), dp(24), dp(24))
        }

        val foxImage = ImageView(this).apply {
            setImageResource(mood.faceRes)
            contentDescription = "Лиса: ${mood.label}"
        }
        layout.addView(foxImage, LinearLayout.LayoutParams(dp(220), dp(220)))

        val statusText = TextView(this).apply {
            textSize = 18f
            gravity = Gravity.CENTER
            text = if (hasAccess) {
                "Настроение: ${mood.label}\n\n" +
                    "Экранное время сегодня: " +
                    ScreenTimeReader.formatDuration(screenTime)
            } else {
                "Чтобы показывать экранное время, разреши приложению " +
                    "доступ к статистике использования."
            }
        }
        layout.addView(
            statusText,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(16) }
        )

        if (!hasAccess) {
            val settingsButton = Button(this).apply {
                text = "Открыть настройки доступа"
                setOnClickListener {
                    startActivity(Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS))
                }
            }
            layout.addView(
                settingsButton,
                LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.WRAP_CONTENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { topMargin = dp(16) }
            )
        }

        if (!hasWidgetOnScreen()) {
            val pinButton = Button(this).apply {
                text = "Поставить виджет на экран"
                setOnClickListener {
                    if (!requestPinWidget()) {
                        Toast.makeText(
                            this@MainActivity,
                            "Лаунчер не умеет добавлять виджеты сам. Зажми пустое место на рабочем столе, выбери Виджеты и найди лису.",
                            Toast.LENGTH_LONG
                        ).show()
                    }
                }
            }
            layout.addView(
                pinButton,
                LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.WRAP_CONTENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { topMargin = dp(16) }
            )
        }

        val refreshButton = Button(this).apply {
            text = "Обновить виджет"
            setOnClickListener { refreshWidgetAndScreen() }
        }
        layout.addView(
            refreshButton,
            LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.WRAP_CONTENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(8) }
        )

        setContentView(layout)
    }
}
