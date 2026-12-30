// java-kind: library

package com.example;

import java.util.List;
import java.util.function.Function;

public class InnerForeachClash {
    Function<List<String>, String> make(String item) {
        return new Function<List<String>, String>() {
            @Override
            public String apply(List<String> a) {
                for (String item : a) {
                    return item;
                }
                return null;
            }
        };
    }
}
