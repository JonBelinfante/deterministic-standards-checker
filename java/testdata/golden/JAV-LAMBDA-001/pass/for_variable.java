// java-kind: library

package com.example;

import java.util.function.Function;

public class ForVariable {
    Function<Integer, Integer> make() {
        for (int i = 0; i < 3; i++) {
            return new Function<Integer, Integer>() {
                @Override
                public Integer apply(Integer i) {
                    return i;
                }
            };
        }
        return null;
    }
}
