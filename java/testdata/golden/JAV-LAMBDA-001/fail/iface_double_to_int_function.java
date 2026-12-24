// java-kind: library

package com.example;

import java.util.function.DoubleToIntFunction;

public class IfaceDoubleToIntFunction {
    DoubleToIntFunction make() {
        return new DoubleToIntFunction() {
            @Override
            public int applyAsInt(double a) {
                return 1;
            }
        };
    }
}
