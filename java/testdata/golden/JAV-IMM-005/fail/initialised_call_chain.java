// java-kind: library

package com.example;

import java.util.List;

public class InitialisedCallChain {
    private static final List<String> NAMES = Registry.open().list();
    private static final List<String> CODES = Registry.List().of("a");

    public static List<String> names() {
        return NAMES;
    }

    public static List<String> codes() {
        return CODES;
    }

    private static class Registry {
        private static Registry open() {
            return new Registry();
        }

        private static Registry List() {
            return new Registry();
        }

        private List<String> list() {
            return List.of("a");
        }

        private List<String> of(String name) {
            return List.of(name);
        }
    }
}
