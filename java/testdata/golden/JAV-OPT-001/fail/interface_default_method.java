// java-kind: library

package com.example;

import java.util.List;

public interface InterfaceDefaultMethod {
    default List<String> find() {
        return null;
    }
}
