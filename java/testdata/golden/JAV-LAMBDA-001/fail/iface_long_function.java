// java-kind: library

package com.example;

import java.util.function.LongFunction;

public class IfaceLongFunction {
    LongFunction<String> make() {
        return new LongFunction<String>() {
            @Override
            public String apply(long a) {
                return "x";
            }
        };
    }
}
