// java-kind: library

package com.example;

public class FieldChain {
    public boolean ready(Holder holder) {
        return holder != null && holder.value != null;
    }
}
