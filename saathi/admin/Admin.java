import java.sql.*;
import java.util.Scanner;

public class Admin {
    public static void main(String[] args) throws SQLException {
        String user = System.getenv().getOrDefault("DB_USER", "root");
        String pass = System.getenv().getOrDefault("DB_PASSWORD", "");
        try (Connection db = DriverManager.getConnection("jdbc:mysql://localhost:3306/saathi", user, pass);
             Scanner in = new Scanner(System.in)) {
            while (true) {
                System.out.print("\n1 List  2 Add  3 Delete  4 Mood report  0 Exit: ");
                String c = in.nextLine().trim();
                if (c.equals("0")) return;
                try {
                    if (c.equals("1")) show(db, "SELECT id, name, phone, verified_on FROM helplines");
                    else if (c.equals("4")) show(db, "SELECT mood, COUNT(*) FROM moods GROUP BY mood");
                    else if (c.equals("2")) {
                        try (PreparedStatement p = db.prepareStatement(
                                "INSERT INTO helplines(name,phone,info,verified_on) VALUES(?,?,?,CURDATE())")) {
                            String[] labels = {"Name", "Phone", "Info"};
                            for (int i = 0; i < 3; i++) {
                                System.out.print(labels[i] + ": ");
                                p.setString(i + 1, in.nextLine().trim());
                            }
                            p.executeUpdate();
                            System.out.println("Added.");
                        }
                    } else if (c.equals("3")) {
                        System.out.print("ID: ");
                        try (PreparedStatement p = db.prepareStatement("DELETE FROM helplines WHERE id=?")) {
                            p.setInt(1, Integer.parseInt(in.nextLine().trim()));
                            System.out.println(p.executeUpdate() + " deleted.");
                        }
                    }
                } catch (SQLException | NumberFormatException e) {
                    System.out.println("Error: " + e.getMessage());
                }
            }
        }
    }

    static void show(Connection db, String sql) throws SQLException {
        try (Statement s = db.createStatement(); ResultSet r = s.executeQuery(sql)) {
            int n = r.getMetaData().getColumnCount();
            while (r.next()) {
                for (int i = 1; i <= n; i++) System.out.print(r.getString(i) + "  ");
                System.out.println();
            }
        }
    }
}
