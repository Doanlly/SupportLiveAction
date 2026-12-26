package app.livedirector.billing.entitlement

import kotlinx.coroutines.flow.StateFlow

/**
 * Non-Unit Interface.
 * Port of F13 BillingEntitlement (SP-13).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface EntitlementRepository {
    /** Current plan of the user; a guest is always FREE. */
    public fun current(): StateFlow<Entitlement>
}
