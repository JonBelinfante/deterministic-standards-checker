// java-kind: library
// A library with private members that look unused: a framework or the JDK uses them.

package com.example.classes;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Version;
import java.io.IOException;
import java.io.ObjectInputStream;
import java.io.Serializable;
import java.util.List;

/**
 * An account that is kept in a database and in a session.
 */
@Entity
public class FrameworkMembers implements Serializable {

  private static final long serialVersionUID = 1L;

  @Id
  private Long id;

  @Version
  private long revision;

  private String owner = "";
  private transient String label = "";

  /**
   * Gives the number of the account.
   *
   * @return the number, or null before the account is stored
   */
  public Long getId() {
    return id;
  }

  /**
   * Gives the label that is shown for the account.
   *
   * @return the label
   */
  public String getLabel() {
    return label;
  }

  /**
   * Changes the owner of the account.
   *
   * @param newOwner the name of the new owner
   */
  public void changeOwner(String newOwner) {
    owner = newOwner.strip();
    label = createLabel();
  }

  /**
   * Formats notes on the account.
   *
   * @param notes the notes
   * @return each note with the label of the account before it
   */
  public List<String> formatNotes(List<String> notes) {
    return notes.stream().map(this::addLabel).toList();
  }

  private String addLabel(String note) {
    return label + ": " + note;
  }

  private String createLabel() {
    return "account of " + owner;
  }

  private void readObject(ObjectInputStream input) throws IOException, ClassNotFoundException {
    input.defaultReadObject();
    label = createLabel();
  }
}
