// java-kind: library

package com.example;

import java.util.List;
import javax.crypto.spec.DESKeySpec;
import javax.crypto.spec.GCMParameterSpec;

public class OtherSpecs {
    public List<Object> build() throws Exception {
        GCMParameterSpec gcm = new GCMParameterSpec(128, "0123456789ab".getBytes());
        DESKeySpec des = new DESKeySpec("12345678".getBytes());
        return List.of(gcm, des);
    }
}
