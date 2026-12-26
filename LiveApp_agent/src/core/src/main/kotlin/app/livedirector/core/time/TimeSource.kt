package app.livedirector.core.time

/**
 * Non-Unit Interface.
 * Port of module core (SP-18).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface TimeSource {
    /** Wall clock in milliseconds. */
    public fun nowMs(): Long

    /** Monotonic clock in nanoseconds. */
    public fun elapsedNanos(): Long
}
