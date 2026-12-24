// java-kind: library

package com.example;

import java.util.function.ToIntFunction;

public class IfaceToIntFunction {
    ToIntFunction<String> make() {
        return new ToIntFunction<String>() {
            @Override
            public int applyAsInt(String a) {
                return 1;
            }
        };
    }
}
