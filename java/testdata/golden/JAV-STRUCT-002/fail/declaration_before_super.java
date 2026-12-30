// java-kind: library

package com.example;

public class DeclarationBeforeSuper extends Base {
    DeclarationBeforeSuper(int size) {
        int doubled = size * 2;
        super(doubled);
    }
}
