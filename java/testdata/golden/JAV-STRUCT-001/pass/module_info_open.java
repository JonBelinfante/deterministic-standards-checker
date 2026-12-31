import com.example.spi.Codec;
import java.lang.Deprecated;

/** The example module. */
@Deprecated
open module com.example.app {
    requires java.logging;
    uses Codec;
}
