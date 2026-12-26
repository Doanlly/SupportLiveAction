package app.livedirector.core.product

/**
 * Non-Unit Interface.
 * Port of F02 SessionSetup (SP-03).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface ProductRepository {
    /** Products of one session. */
    public suspend fun products(sessionId: String): List<ProductRecord>
}
