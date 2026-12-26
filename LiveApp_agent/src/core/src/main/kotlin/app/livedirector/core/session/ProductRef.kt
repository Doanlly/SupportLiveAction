package app.livedirector.core.session

/**
 * Non-Unit Model.
 * Light snapshot of a product of a session (shared_ports section 2, owner F02).
 */
public data class ProductRef(val id: String, val name: String, val category: String, val pinCode: String?)
