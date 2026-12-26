package app.livedirector.matcher.model

/**
 * Non-Unit Model. A keyword the user added on the device.
 *
 * @property severity chosen level, or null when the user did not choose one.
 */
public data class PersonalKeyword(val id: String, val phrase: String, val severity: Int?, val ownerId: String)
