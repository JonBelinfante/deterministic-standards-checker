// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Function;

public class ForeachVariable {
    Function<String, String> make(List<String> items) {
        for (String item : items) {
            return new Function<String, String>() {
                @Override
                public String apply(String item) {
                    return item;
                }
            };
        }
        return null;
    }
}
