// java-kind: library

package com.example;

import java.util.function.Function;

public class NewType {
    record Item(String name) {
    }

    Function<String, Item> maker() {
        return s -> new Item(s);
    }
}
