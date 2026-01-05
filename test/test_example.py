import pytest
# Assert is for validate some type of data condition
def test_equal_or_not_equal():
    assert 3 == 3

# Basics
def test_isinstance():
    assert isinstance("FastAPI",str)
    assert not isinstance("10",int)

def test_isboolean():
    validate = True 
    assert validate is True
    assert ('hello' == 'world') is False

def test_type():
    assert type("API" is str)
    assert type("API" is not int)

def test_geaater_less_thean():
    assert (7 > 3) is True
    assert 5 < 10

class Student:
    def __init__(self,first_name:str,last_name:str,major:str,year:int):
        self.first_name = first_name
        self.last_name = last_name
        self.major = major
        self.year = year

def test_person_initialization():
    p = Student("John","Doe","Computer Science",2)
    assert p.first_name == "John", "First name should be John"
    assert p.last_name == "Doe", "Last name should be Doe"
    assert p.major == "Computer Science"
    assert p.year == 2

@pytest.fixture 

def sample_student():
    return Student("Jane","Smith","Mathematics",3)

def test_sample_student(sample_student):
    assert sample_student.first_name == "Jane", "First name should be Jane"
    assert sample_student.last_name == "Smith", "Last name should be Smith" 
    assert sample_student.major == "Mathematics"
    assert sample_student.year == 3
