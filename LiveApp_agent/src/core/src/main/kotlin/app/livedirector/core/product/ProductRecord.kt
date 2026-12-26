package app.livedirector.core.product

/**
 * Non-Unit Model.
 * Product of a session (shared_ports section 2, owner F02).
 */
public data class ProductRecord(val id: String, val name: String, val category: String, val pinCode: String?)
