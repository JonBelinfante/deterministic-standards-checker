// java-kind: library

package com.example;

import java.util.function.Function;

public class BodylessNewArguments {
    static class Item {
        Item(Function<String, String> f) {
        }
    }

    Item make(String a) {
        return new Item(new Function<String, String>() {
            @Override
            public String apply(String a) {
                return a;
            }
        });
    }
}
