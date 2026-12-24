// java-kind: library

package com.example;

import java.util.function.Function;

public class ClosedBlockLocal {
    void make() {
        {
            String text = "x";
        }
        Function<String, String> f = new Function<String, String>() {
            @Override
            public String apply(String a) {
                String text = a;
                return text;
            }
        };
    }
}
