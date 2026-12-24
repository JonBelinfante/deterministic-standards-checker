// java-kind: library

package com.example;

import java.util.function.Function;

public class InterveningClassParam {
    void make(String a) {
        class Local {
            Function<String, String> build() {
                return new Function<String, String>() {
                    @Override
                    public String apply(String a) {
                        return a;
                    }
                };
            }
        }
    }
}
