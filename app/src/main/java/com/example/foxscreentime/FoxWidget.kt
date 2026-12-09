package com.example.foxscreentime

import android.content.Context
import androidx.compose.runtime.Composable
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.glance.GlanceId
import androidx.glance.GlanceModifier
import androidx.glance.Image
import androidx.glance.ImageProvider
import androidx.glance.appwidget.GlanceAppWidget
import androidx.glance.appwidget.GlanceAppWidgetReceiver
import androidx.glance.appwidget.cornerRadius
import androidx.glance.appwidget.provideContent
import androidx.glance.layout.Box
import androidx.glance.layout.Column
import androidx.glance.layout.ContentScale
import androidx.glance.layout.Row
import androidx.glance.layout.Spacer
import androidx.glance.layout.fillMaxHeight
import androidx.glance.layout.fillMaxSize
import androidx.glance.layout.padding
import androidx.glance.text.FontWeight
import androidx.glance.text.Text
import androidx.glance.text.TextStyle
import androidx.glance.unit.ColorProvider

class FoxWidget : GlanceAppWidget() {

    override suspend fun provideGlance(context: Context, id: GlanceId) {
        val hasAccess = ScreenTimeReader.hasUsageAccess(context)
        val screenTimeMillis = ScreenTimeReader.getTodayScreenTimeMillis(context)
        val mood = FoxMoods.forScreenTime(screenTimeMillis)

        provideContent {
            FoxContent(
                mood = mood,
                hasAccess = hasAccess,
                screenTimeMillis = screenTimeMillis
            )
        }
    }
}

@Composable
private fun FoxContent(
    mood: FoxMood,
    hasAccess: Boolean,
    screenTimeMillis: Long
) {
    val textColor = ColorProvider(mood.textColor)

    Box(
        modifier = GlanceModifier
            .fillMaxSize()
            .cornerRadius(22.dp)
    ) {
        // Фон: небо, погода и лиса нарисованы в одной картинке
        Image(
            provider = ImageProvider(mood.sceneRes),
            contentDescription = "Лиса: ${mood.label}",
            modifier = GlanceModifier.fillMaxSize(),
            contentScale = ContentScale.Crop
        )

        // Текст занимает левую половину, правая остаётся лисе
        Row(
            modifier = GlanceModifier
                .fillMaxSize()
                .padding(start = 16.dp, top = 12.dp, end = 8.dp, bottom = 12.dp)
        ) {
            Column(
                modifier = GlanceModifier
                    .defaultWeight()
                    .fillMaxHeight()
            ) {
                Text(
                    text = mood.title,
                    style = TextStyle(
                        color = textColor,
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold
                    )
                )

                Spacer(modifier = GlanceModifier.defaultWeight())

                Text(
                    text = if (hasAccess) {
                        ScreenTimeReader.formatDuration(screenTimeMillis)
                    } else {
                        "Нет доступа"
                    },
                    style = TextStyle(
                        color = textColor,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold
                    )
                )

                Text(
                    text = if (hasAccess) {
                        "экранное время сегодня"
                    } else {
                        "открой приложение"
                    },
                    style = TextStyle(
                        color = textColor,
                        fontSize = 11.sp
                    )
                )
            }

            Spacer(modifier = GlanceModifier.defaultWeight())
        }
    }
}

class FoxWidgetReceiver : GlanceAppWidgetReceiver() {
    override val glanceAppWidget: GlanceAppWidget = FoxWidget()
}
