// java-kind: library

package com.example;

import java.util.function.ToLongFunction;

public class IfaceToLongFunction {
    ToLongFunction<String> make() {
        return new ToLongFunction<String>() {
            @Override
            public long applyAsLong(String a) {
                return 1L;
            }
        };
    }
}
