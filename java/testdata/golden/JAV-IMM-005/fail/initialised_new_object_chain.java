// java-kind: library

package com.example;

import java.util.List;

public class InitialisedNewObjectChain {
    private static final List<String> NAMES = new Maker().of("a");

    public static List<String> names() {
        return NAMES;
    }

    private static class Maker {
        private List<String> of(String name) {
            return List.of(name);
        }
    }
}
