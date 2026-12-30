// java-kind: library

package com.example;

import java.util.function.Function;

public class NestedAnonymousArguments {
    static class Item {
        Item(Function<Integer, Integer> f) {
        }
    }

    void m(int x) {
        Item item = new Item(new Function<Integer, Integer>() {
            @Override
            public Integer apply(Integer a) {
                int x = a;
                return x;
            }
        }) {
        };
    }
}
