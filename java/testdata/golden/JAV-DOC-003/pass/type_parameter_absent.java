// java-kind: library

package com.example;

import java.util.List;

/** Holder. */
public class TypeParameterAbsent {
    /**
     * Returns the first item.
     *
     * @param items the items
     * @return the first item
     */
    public <T> T first(List<T> items) {
        return items.get(0);
    }
}
