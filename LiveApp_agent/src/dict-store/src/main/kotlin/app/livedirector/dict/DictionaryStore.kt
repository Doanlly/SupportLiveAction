package app.livedirector.dict

import app.livedirector.matcher.model.DictionarySnapshot

/**
 * Non-Unit Interface.
 * Port of the DictionaryStore component (module dict-store).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface DictionaryStore {
    /** Active dictionary: entries, allowlist and mandatory phrases. */
    public suspend fun snapshot(): DictionarySnapshot
}
