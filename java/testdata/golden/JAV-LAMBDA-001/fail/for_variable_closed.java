// java-kind: library

package com.example;

import java.util.function.Function;

public class ForVariableClosed {
    Function<Integer, Integer> make() {
        for (int i = 0; i < 3; i++) {
            step();
        }
        return new Function<Integer, Integer>() {
            @Override
            public Integer apply(Integer i) {
                return i;
            }
        };
    }

    void step() {
    }
}
