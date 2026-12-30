// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ShadowingNames {
    private final List<String> names;

    public ShadowingNames(List<String> names) {
        this.names = names;
    }

    public List<String> pick(List<String> names) {
        return names;
    }

    public List<String> local() {
        List<String> names = new ArrayList<>();
        return names;
    }
}
