package app.livedirector.billing.entitlement

import app.livedirector.matcher.model.Plan

/**
 * Non-Unit Model.
 * Plan of the user (shared_ports section 2, owner F13).
 */
public data class Entitlement(val plan: Plan, val expiresAtMs: Long?, val verifiedAtMs: Long?, val isPro: Boolean)
