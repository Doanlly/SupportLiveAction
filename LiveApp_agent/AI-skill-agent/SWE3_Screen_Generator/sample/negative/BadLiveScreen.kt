// NEGATIVE FIXTURE — cố ý vi phạm để chứng minh check_compose_screen.py bắt được lỗi. KHÔNG dùng làm mã thật.
// Comment này chứa "!!" và Color(0xFF000000) và "#FF0000" nhưng KHÔNG được bị tính là lỗi.
package app.livedirector.ui.live

import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import app.livedirector.data.session.SessionRepository
import app.livedirector.domain.live.GetSentencesUseCase

@Composable
fun BadLiveScreen(viewModel: LiveViewModel, modifier: Modifier = Modifier) {
    val state = viewModel.uiState.value!!
    Toast.makeText(context, "Xin chào", 0)
    Button(onClick = { }, modifier = Modifier.size(48.dp)) {
        Text("Phòng vắng", fontSize = 20.sp)
    }
    Button(onClick = { }) { Text(text = stringResource(R.string.ok)) }
    Icon(imageVector = icon)
    val BLINK_HZ = 5
    val a = infiniteRepeatable<Float>(animation = tween(durationMillis = 100), repeatMode = RepeatMode.Reverse)
    Modifier.background(Color(0xFFFFFFFF)).background(Color.Red).background(Color.Transparent)
    val c = "#FF0000"
    val ok = "đây là chuỗi dữ liệu có !! bên trong nhưng không phải lệnh và không nằm trong Text"
}
