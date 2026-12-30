// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Function;

public class ForeachVariableClosed {
    Function<String, String> make(List<String> items) {
        for (String item : items) {
            step();
        }
        return new Function<String, String>() {
            @Override
            public String apply(String item) {
                return item;
            }
        };
    }

    void step() {
    }
}
