// java-kind: library

package com.example;

import java.util.function.ToDoubleFunction;

public class IfaceToDoubleFunction {
    ToDoubleFunction<String> make() {
        return new ToDoubleFunction<String>() {
            @Override
            public double applyAsDouble(String a) {
                return 1.0;
            }
        };
    }
}
