// java-kind: library

package com.example;

import java.util.function.Function;

public class InnerCatchClash {
    Function<String, String> make(String e) {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                try {
                    step();
                } catch (Exception e) {
                    return a;
                }
                return a;
            }
        };
    }

    void step() {
    }
}
