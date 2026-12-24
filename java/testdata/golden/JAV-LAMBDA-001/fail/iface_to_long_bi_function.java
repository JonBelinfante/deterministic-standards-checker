// java-kind: library

package com.example;

import java.util.function.ToLongBiFunction;

public class IfaceToLongBiFunction {
    ToLongBiFunction<String, String> make() {
        return new ToLongBiFunction<String, String>() {
            @Override
            public long applyAsLong(String a, String b) {
                return 1L;
            }
        };
    }
}
