package app.livedirector.live.log

import app.livedirector.core.dispatch.AppDispatchers
import app.livedirector.core.time.TimeSource
import app.livedirector.live.guardian.ViolationJournal
import java.io.File
import java.io.IOException
import javax.inject.Inject
import javax.inject.Named
import javax.inject.Singleton
import kotlinx.coroutines.withContext

private const val DAY_MS = 86_400_000L
private val FILE_NAME = Regex("""guardian-(\d+)\.log""")

/**
 * Technical log in plain files of the app-private directory, one file per day, kept 30 days. It does not use Room
 * because it must work when the database fails.
 *
 * Unit ID: `CMP_LIVE_UT_006`
 */
@Singleton
public class GuardianTechLog @Inject constructor(
    @param:Named("guardianTechLogDir") private val directory: File,
    private val dispatchers: AppDispatchers,
    private val time: TimeSource,
) {
    /** Writes that failed; there is nowhere else to report them. */
    @Volatile
    public var failedWrites: Int = 0
        private set

    /**
     * Method ID: `CMP_LIVE_UT_006_MT_001`
     */
    public suspend fun write(entry: TechLogEntry) {
        withContext(dispatchers.io()) {
            try {
                directory.mkdirs()
                deleteExpired(time.nowMs() - ViolationJournal.TECH_LOG_RETENTION_MS)
                val file = File(directory, "guardian-${entry.atMs / DAY_MS}.log")
                file.appendText("${entry.atMs}\t${entry.source}\t${entry.code}\n")
            } catch (e: IOException) {
                failedWrites += 1
            }
        }
    }

    /**
     * Method ID: `CMP_LIVE_UT_006_MT_002`
     */
    public suspend fun purgeOlderThan(cutoffMs: Long): Int = withContext(dispatchers.io()) {
        deleteExpired(cutoffMs)
    }

    /**
     * Deletes the files whose whole day is older than the cutoff. Other files are left alone.
     *
     * Method ID: `CMP_LIVE_UT_006_MT_003`
     */
    private fun deleteExpired(cutoffMs: Long): Int {
        var deleted = 0
        for (file in directory.listFiles().orEmpty()) {
            val day = FILE_NAME.matchEntire(file.name)?.groupValues?.get(1)?.toLongOrNull() ?: continue
            if ((day + 1) * DAY_MS <= cutoffMs && file.delete()) deleted += 1
        }
        return deleted
    }
}
