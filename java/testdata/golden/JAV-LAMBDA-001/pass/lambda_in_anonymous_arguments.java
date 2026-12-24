// java-kind: library

package com.example;

import java.util.function.Function;

public class LambdaInAnonymousArguments {
    static class Item {
        Item(Function<String, Function<String, String>> f) {
        }
    }

    Item make() {
        return new Item(x -> new Function<String, String>() {
            @Override
            public String apply(String x) {
                return x;
            }
        }) {
        };
    }
}
