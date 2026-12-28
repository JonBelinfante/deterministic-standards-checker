// java-kind: library

package com.example;

import java.util.List;

public class InitialisedChainCopy {
    private static final List<String> NAMES = Registry.open().copyNames();

    public static List<String> names() {
        return NAMES;
    }

    private static class Registry {
        private static Registry open() {
            return new Registry();
        }

        private List<String> copyNames() {
            return List.of("a");
        }
    }
}
