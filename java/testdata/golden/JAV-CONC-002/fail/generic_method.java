// java-kind: library

package com.example;

import java.util.List;

public class GenericMethod {
    public synchronized <T> T first(List<T> items) {
        return items.get(0);
    }
}
