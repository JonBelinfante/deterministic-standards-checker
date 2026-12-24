// java-kind: library

package com.example;

import java.util.function.Function;

public class NearestMethodParam {
    void make() {
        class Local {
            Function<String, String> build(String a) {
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
