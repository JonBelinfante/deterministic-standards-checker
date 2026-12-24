// java-kind: library

package com.example;

import java.util.ArrayList;

public class ReturnArrayList {
    private final ArrayList<String> names;

    public ReturnArrayList(ArrayList<String> names) {
        this.names = names;
    }

    public ArrayList<String> names() {
        return names;
    }
}
