// java-kind: library

package com.example;

import java.util.Collections;
import java.util.List;

public class SynchronizedWrapper {
    private final List<String> names;

    public SynchronizedWrapper(List<String> names) {
        this.names = Collections.synchronizedList(names);
    }

    public List<String> names() {
        return names;
    }
}
