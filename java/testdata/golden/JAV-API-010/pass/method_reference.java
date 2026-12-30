// java-kind: library

package com.example;

import java.util.List;

public class MethodReference {
    public void run(List<String> names) {
        names.forEach(String::getBytes);
    }
}
