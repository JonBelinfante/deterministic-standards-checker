// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ArgumentAndReturn {
    List<String> create() {
        return new ArrayList<String>();
    }

    void run() {
        copy(new ArrayList<String>());
    }

    List<String> copy(List<String> source) {
        return source;
    }
}
