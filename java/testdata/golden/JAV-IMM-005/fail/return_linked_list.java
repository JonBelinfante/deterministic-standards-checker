// java-kind: library

package com.example;

import java.util.LinkedList;

public class ReturnLinkedList {
    private final LinkedList<String> names;

    public ReturnLinkedList(LinkedList<String> names) {
        this.names = names;
    }

    public LinkedList<String> names() {
        return names;
    }
}
