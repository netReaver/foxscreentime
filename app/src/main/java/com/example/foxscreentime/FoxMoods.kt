package com.example.foxscreentime

import androidx.annotation.DrawableRes
import androidx.compose.ui.graphics.Color

/** Одно из 8 состояний лисы. Чем больше экранного времени, тем ей хуже. */
data class FoxMood(
    val label: String,
    val title: String,
    @DrawableRes val faceRes: Int,
    @DrawableRes val sceneRes: Int,
    val textColor: Color
)

object FoxMoods {

    private val darkText = Color(0xFF14284B)
    private val lightText = Color(0xFFFFFFFF)

    val all: List<FoxMood> = listOf(
        FoxMood("Отличное", "Всё отлично!", R.drawable.fox_1, R.drawable.scene_1, darkText),
        FoxMood("Хорошее", "Так держать!", R.drawable.fox_2, R.drawable.scene_2, darkText),
        FoxMood("Немного устала", "Немного устала", R.drawable.fox_3, R.drawable.scene_3, darkText),
        FoxMood("Устала", "Давай перерыв?", R.drawable.fox_4, R.drawable.scene_4, darkText),
        FoxMood("Утомлена", "Мне тяжело...", R.drawable.fox_5, R.drawable.scene_5, lightText),
        FoxMood("Очень устала", "Хватит, прошу...", R.drawable.fox_6, R.drawable.scene_6, lightText),
        FoxMood("Плохо", "Мне плохо...", R.drawable.fox_7, R.drawable.scene_7, lightText),
        FoxMood("Ужасное", "Пожалуйста...", R.drawable.fox_8, R.drawable.scene_8, lightText)
    )

    // Верхние границы (включительно): до 30 мин, 1 ч, 2 ч, 3 ч, 4 ч, 5 ч, 6 ч. Больше 6 ч: последнее состояние.
    private val upperBoundsMillis = listOf(
        30L * 60_000L,
        60L * 60_000L,
        2L * 60L * 60_000L,
        3L * 60L * 60_000L,
        4L * 60L * 60_000L,
        5L * 60L * 60_000L,
        6L * 60L * 60_000L
    )

    fun forScreenTime(screenTimeMillis: Long): FoxMood {
        val index = upperBoundsMillis.indexOfFirst { screenTimeMillis <= it }
        return all[if (index >= 0) index else all.lastIndex]
    }
}
