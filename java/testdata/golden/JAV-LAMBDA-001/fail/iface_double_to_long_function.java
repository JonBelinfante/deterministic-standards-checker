// java-kind: library

package com.example;

import java.util.function.DoubleToLongFunction;

public class IfaceDoubleToLongFunction {
    DoubleToLongFunction make() {
        return new DoubleToLongFunction() {
            @Override
            public long applyAsLong(double a) {
                return 1L;
            }
        };
    }
}
