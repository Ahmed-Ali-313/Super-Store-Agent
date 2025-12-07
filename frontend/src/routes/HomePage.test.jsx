import { render, screen, fireEvent } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import HomePage from './HomePage';
import { UserRoleProvider } from '../context/UserRoleContext';

// Mock react-router-dom's useNavigate
const mockedUseNavigate = jest.fn();
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useNavigate: () => mockedUseNavigate,
}));

describe('HomePage', () => {
  beforeEach(() => {
    mockedUseNavigate.mockClear(); // Clear mock calls before each test
  });

  it('renders the Superstore Agent heading', () => {
    render(
      <UserRoleProvider>
        <BrowserRouter>
          <HomePage />
        </BrowserRouter>
      </UserRoleProvider>
    );
    expect(screen.getByText(/Superstore Agent/i)).toBeInTheDocument();
  });

  it('renders "Welcome to the Superstore Agent!" paragraph', () => {
    render(
      <UserRoleProvider>
        <BrowserRouter>
          <HomePage />
        </BrowserRouter>
      </UserRoleProvider>
    );
    expect(screen.getByText(/Welcome to the Superstore Agent!/i)).toBeInTheDocument();
  });

  it('renders Customer and Admin role selection buttons', () => {
    render(
      <UserRoleProvider>
        <BrowserRouter>
          <HomePage />
        </BrowserRouter>
      </UserRoleProvider>
    );
    expect(screen.getByRole('button', { name: /Customer/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Admin/i })).toBeInTheDocument();
  });

  it('navigates to /customer when Customer button is clicked', () => {
    render(
      <UserRoleProvider>
        <BrowserRouter>
          <HomePage />
        </BrowserRouter>
      </UserRoleProvider>
    );
    fireEvent.click(screen.getByRole('button', { name: /Customer/i }));
    expect(mockedUseNavigate).toHaveBeenCalledWith('/customer');
  });

  it('navigates to /admin when Admin button is clicked', () => {
    render(
      <UserRoleProvider>
        <BrowserRouter>
          <HomePage />
        </BrowserRouter>
      </UserRoleProvider>
    );
    fireEvent.click(screen.getByRole('button', { name: /Admin/i }));
    expect(mockedUseNavigate).toHaveBeenCalledWith('/admin');
  });
});
