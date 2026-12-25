// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class LookAlikes {
    private final List<String> items = Collections.synchronizedList(new ArrayList<>());

    public List<String> synchronizedCopy() {
        return List.copyOf(items);
    }
}
