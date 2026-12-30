// java-kind: library

package com.example;

import java.util.function.Function;

public class TwoConstructors {
    static class Item {
        Item(String name) {
        }

        Item(int id) {
        }
    }

    Function<String, Item> maker() {
        return s -> new Item(s);
    }
}
