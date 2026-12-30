// java-kind: library

package com.example;

import java.util.function.DoubleFunction;

public class IfaceDoubleFunction {
    DoubleFunction<String> make() {
        return new DoubleFunction<String>() {
            @Override
            public String apply(double a) {
                return "x";
            }
        };
    }
}
