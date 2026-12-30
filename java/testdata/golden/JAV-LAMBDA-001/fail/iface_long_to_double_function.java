// java-kind: library

package com.example;

import java.util.function.LongToDoubleFunction;

public class IfaceLongToDoubleFunction {
    LongToDoubleFunction make() {
        return new LongToDoubleFunction() {
            @Override
            public double applyAsDouble(long a) {
                return 1.0;
            }
        };
    }
}
