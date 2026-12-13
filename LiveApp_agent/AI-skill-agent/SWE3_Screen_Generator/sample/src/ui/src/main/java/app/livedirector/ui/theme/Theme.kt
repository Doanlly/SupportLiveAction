package app.livedirector.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

/** Kích thước chuẩn (rules/01 §3). */
@Immutable
class LdDimens(
    val liveTouchMin: Dp = 64.dp,
    val preLiveTouchMin: Dp = 48.dp,
    val liveSpacing: Dp = 8.dp,
    val panicBarThickness: Dp = 120.dp,
    val alertBorder: Dp = 6.dp,
    val screenPadding: Dp = 16.dp,
)

internal val LocalLdDimens = staticCompositionLocalOf { LdDimens() }

/** Truy cập token: `LdTheme.colors.accent`, `LdTheme.typography.banner`, `LdTheme.dimens.liveTouchMin`. */
object LdTheme {
    val colors: LdColors
        @Composable @ReadOnlyComposable get() = LocalLdColors.current
    val typography: LdTypography
        @Composable @ReadOnlyComposable get() = LocalLdTypography.current
    val dimens: LdDimens
        @Composable @ReadOnlyComposable get() = LocalLdDimens.current
}

/** Theme gốc — luôn tối (Pure Black), không dynamic color, không đọc isSystemInDarkTheme (rules/01 §2). */
@Composable
fun LdTheme(content: @Composable () -> Unit) {
    val colors = LdColors()
    val type = LdTypography()
    val scheme = darkColorScheme(
        primary = colors.accent, onPrimary = colors.onAccent,
        secondary = colors.info, onSecondary = colors.onInfo,
        background = colors.background, onBackground = colors.onBackground,
        surface = colors.background, onSurface = colors.onBackground,
        surfaceVariant = colors.background, onSurfaceVariant = colors.onBackground,
        error = colors.danger, onError = colors.onDanger,
        outline = colors.readLine,
    )
    val material = Typography(
        headlineMedium = type.title, titleLarge = type.title,
        bodyLarge = type.body, bodyMedium = type.body,
        labelLarge = type.button, labelMedium = type.label, labelSmall = type.caption,
    )
    CompositionLocalProvider(
        LocalLdColors provides colors,
        LocalLdTypography provides type,
        LocalLdDimens provides LdDimens(),
    ) {
        MaterialTheme(colorScheme = scheme, typography = material, content = content)
    }
}
