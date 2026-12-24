// java-kind: library

package com.example;

import java.util.function.LongToIntFunction;

public class IfaceLongToIntFunction {
    LongToIntFunction make() {
        return new LongToIntFunction() {
            @Override
            public int applyAsInt(long a) {
                return 1;
            }
        };
    }
}
