// java-kind: library

package com.example;

import java.util.function.Function;

public class InnerPatternClash {
    Function<Object, String> make(String e) {
        return new Function<Object, String>() {
            @Override
            public String apply(Object a) {
                if (a instanceof String e) {
                    return e;
                }
                return null;
            }
        };
    }
}
