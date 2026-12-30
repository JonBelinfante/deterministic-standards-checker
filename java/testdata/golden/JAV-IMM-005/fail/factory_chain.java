// java-kind: library

package com.example;

import java.util.List;

public class FactoryChain {
    private final List<String> items;

    public FactoryChain() {
        this.items = factory().build();
    }

    public List<String> items() {
        return items;
    }

    private static Factory factory() {
        return new Factory();
    }

    private static class Factory {
        private List<String> build() {
            return List.of();
        }
    }
}
