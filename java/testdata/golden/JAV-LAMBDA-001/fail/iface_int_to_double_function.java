// java-kind: library

package com.example;

import java.util.function.IntToDoubleFunction;

public class IfaceIntToDoubleFunction {
    IntToDoubleFunction make() {
        return new IntToDoubleFunction() {
            @Override
            public double applyAsDouble(int a) {
                return 1.0;
            }
        };
    }
}
