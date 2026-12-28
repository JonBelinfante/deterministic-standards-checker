// java-kind: library

package com.example;

import java.nio.charset.StandardCharsets;
import javax.crypto.spec.SecretKeySpec;

public class GetBytesWithCharset {
    public SecretKeySpec key() {
        return new SecretKeySpec("0123456789abcdef".getBytes(StandardCharsets.UTF_8), "AES");
    }
}
