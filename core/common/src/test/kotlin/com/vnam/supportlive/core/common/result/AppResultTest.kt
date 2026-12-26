package com.vnam.supportlive.core.common.result

import kotlin.coroutines.cancellation.CancellationException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class AppResultTest {

    @Test
    fun runCatchingResult_returnsSuccessWhenBlockSucceeds() {
        val result = runCatchingResult { "ok" }
        assertEquals(AppResult.Success("ok"), result)
    }

    @Test
    fun runCatchingResult_returnsErrorWhenBlockThrows() {
        val result = runCatchingResult<String> { error("boom") }
        assertTrue(result is AppResult.Error)
        assertEquals("boom", (result as AppResult.Error).message)
    }

    @Test(expected = CancellationException::class)
    fun runCatchingResult_rethrowsCancellationException() {
        runCatchingResult<Unit> { throw CancellationException("cancelled") }
    }
}
