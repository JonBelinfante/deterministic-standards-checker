// java-kind: library

package com.example;

public class AnnotatedOther {
    @Inject
    private int service;

    @com.example.Marker
    private void hook() {}
}
