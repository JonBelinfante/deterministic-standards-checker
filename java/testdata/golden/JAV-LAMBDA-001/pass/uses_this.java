// java-kind: library

package com.example;

import java.util.function.Function;

public class UsesThis {
    Function<String, String> make() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a + this.hashCode();
            }
        };
    }
}
