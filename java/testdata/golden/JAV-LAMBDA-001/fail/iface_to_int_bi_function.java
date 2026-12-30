// java-kind: library

package com.example;

import java.util.function.ToIntBiFunction;

public class IfaceToIntBiFunction {
    ToIntBiFunction<String, String> make() {
        return new ToIntBiFunction<String, String>() {
            @Override
            public int applyAsInt(String a, String b) {
                return 1;
            }
        };
    }
}
