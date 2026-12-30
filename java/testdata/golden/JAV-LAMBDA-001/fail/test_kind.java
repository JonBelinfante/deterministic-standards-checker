// java-kind: test

package com.example;

import java.util.function.Function;

public class TestKindTest {
    @Test
    void makes() {
        make();
    }

    Function<String, String> make() {
        return new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        };
    }
}
