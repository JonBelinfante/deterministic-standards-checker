// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class InitialisedNewArrayList {
    private final List<String> names = new ArrayList<>();

    public List<String> names() {
        return names;
    }
}
